"""Hold on to your hat. No, hold on to it. It has gone.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "ithungfromarailandithadapropelleroneachend"
SEED = 4002
NAME = "It Was a Train With a Propeller and There Was Only One"
DESCRIPTION = "It is a train and it is hanging up, and it has got a propeller on the front and a propeller on the back. And there was a man near Glasgow, and he thought that trains were too slow. And he put a rail up in the air, on legs, over the top of the ordinary one, so that the coal could go underneath. And it was the shape of a cigar. And it had got armchairs in it, and curtains, and stained glass in the doors. And it was going to do a hundred and twenty miles an hour. And everybody came and had a ride, it was a tiny ride, it was only as long as a few fields. And they all said that it was marvellous. And nobody gave him any money. And it hung there, in a field, for twenty years, and it went rusty. And he sold herbs in a little shop. And they cut it up. And the shed is still there."
SUBJECT = "Bennie Railplane, George Bennie, Milngavie 1930, suspended monorail with propellers"
ORIGIN = {
    "maker": "a man in an armchair, in the sky",
    "today": "chocks away, or whatever it is, let go",
    "needs": "some money, and another one, and a bit more rail",
}
CIGAR, RAIL, PROP = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # that is the train, it is shaped like a cigar, and it hangs down, and the core is where you sit
    PT_ = "it was a train and it was shaped like a cigar"; FY = -800
    prof = lambda x: 520 * max(0.0, 1 - (abs(x) / 1010) ** 3.2) ** 0.55
    for i in range(23):
        x = (i - 11) * 84; R = prof(x)
        if R < 40: continue
        k = max(7, round(math.tau * R / 86)); sl = (prof(x + 20) - prof(x - 20)) / 40
        for n in range(k):
            a = math.tau * (n + 0.5 * (i % 2)) / k; d = P(0, math.sin(a), -math.cos(a)); q = P(x, 0, 0) + d * R
            if np.linalg.norm(q) < 480: q = q * 486 / np.linalg.norm(q)
            if d[2] < 0 and abs(q[1] - 10) < 330 and abs(x) < 390 and math.hypot(x / 400, (q[1] - 10) / 340) < 1: continue
            if np.linalg.norm(q) > 1090: continue
            win = abs(d[1] - 0.12) < 0.13 and abs(x) > 420 and abs(i) % 2 == 0; fill(w, q, W.unit(d - X * sl), W.unit(X + d * sl), (math.tau * R / k * 0.92, 11, 79), W.BLUE if win or (3 * n + i) % 19 == 0 else RAIL if abs(d[1] + 0.42) < 0.12 else PROP if abs(x) > 700 and i % 2 else CIGAR, PT_, 446, 1130)
    for n in range(34): b = math.tau * n / 34; q = P(math.cos(b) * 412, 10 + math.sin(b) * 352, -400); fill(w, q, W.unit(P(math.cos(b) * 0.2, math.sin(b) * 0.4, -1)), W.unit(P(-math.sin(b) * 412, math.cos(b) * 352, 0)), (32, 26, 70), W.BLUE if n % 5 == 0 else RAIL, PT_, 446, 1130)
    # and there are the propellers, there is one on the front and there is one on the back in case
    PP = "it had got a propeller on the front and one on the back"
    for e in (-1, 1):
        o = P(e * 985, 0, 0); ball(o + X * e * 6, P(54, 50, 50), PROP, PP, 24, 13)
        for g in range(4): b = 0.5 + g * math.pi / 2; d = P(0, math.sin(b), math.cos(b)); t = P(0, math.cos(b), -math.sin(b)); [fill(w, o + d * (90 + 74 * m), W.unit(X * e + t * 0.5), d, (56 + 14 * (m == 1) - 10 * (m == 3), 13, 70), W.BLUE if m == 3 else PROP, PP, 446, 1130) for m in range(4) if np.linalg.norm(o + d * (90 + 74 * m)) < 1085]
    # that is the rail, it is up in the air on legs, and the ordinary train goes underneath with the coal
    PR = "it hung from a rail and the rail had got legs like a crane"
    for i in range(23): x = (i - 11) * 88; [fill(w, P(x, y, z), n_, X, (30 if y != 700 else 84, 18, 84), W.BLUE if i % 6 == 0 else RAIL, PR, 446, 1130) for (y, z, n_) in ((640, 0, UP), (830, -50, -Z), (830, 50, Z)) if np.linalg.norm(P(x, y, z)) < 1080]; fill(w, P(x, 735, 0), -Z, W.unit(P(0.55 * (-1) ** i, 1, 0)), (22, 18, 180), RAIL, PR, 446, 1130) if abs(x) < 740 else None
    for x in (-420, 420): [fill(w, P(x, 588 - 44 * m, 0), -Z, UP, (50 - 10 * m, 40, 42), PROP, PR, 446, 1130) for m in range(2)]
    for x in (-690, 690):
        for e in (-1, 1): a_, b_ = P(x, 760, e * 40), P(x, FY, e * 620); L = np.linalg.norm(b_ - a_); d = (b_ - a_) / L; k = round(L / 84); [fill(w, q, W.unit(np.cross(d, X)), d, (44, 34, L / k * 0.93), W.BLUE if i % 5 == 4 else RAIL, PR, 446, 1130) for i in range(k) for q in [a_ + d * L * (i + 0.5) / k] if 560 < np.linalg.norm(q) < 1085]
    PO = "and the ordinary one went underneath with the coal"
    for (i, x) in enumerate((-420, -140, 140, 420)):
        o = P(x, FY + 90, -640); [fill(w, o + n_ * H + s_ * (g - (kk - 1) / 2) * 78, n_, s_, (92, 14, 74), W.BLUE if g == 1 and i % 2 else (PROP, CIGAR)[i % 2], PO, 446, 1130) for (n_, s_, H, kk) in ((-Z, X, 74, 3), (Z, X, 74, 3), (X, Z, 118, 2), (-X, Z, 118, 2)) for g in range(kk)]; [ball(o + P(-70 + 48 * g, 60 + 14 * (g % 2), 20 * math.sin(g * 3)), P(34, 30, 34), RAIL, PO, 14, 13) for g in range(4)]; [fill(w, o + P(sx * 72 + math.cos(b) * 34, -62 + math.sin(b) * 34, -92), P(math.cos(b), math.sin(b), 0), P(-math.sin(b), math.cos(b), 0), (18, 15, 24), RAIL, PO, 446, 1130) for sx in (-1, 1) for b in [math.tau * n / 7 for n in range(7)]]
    for (i, (x, z, C)) in enumerate(((-560, -400, PROP), (590, -420, CIGAR), (-240, 560, PROP), (260, 600, CIGAR), (0, 700, PROP))): c = P(x, FY + 14, z); f = W.unit(P(-0.3 * x, 0, -400)); man(w, c, UP, f, C, 1.6, ((0.5, 2.0), (0.3, 0.3)), 0.1, part="everybody came and had a go and they said marvellous"); hd(c + UP * 314, 46, W.unit(f + UP * 0.6), W.BLUE, RAIL, "everybody came and had a go and they said marvellous", i % 2 == 0)
    for i in range(24):
        for j_ in range(24):
            x, z = (i - 11.5) * 88, (j_ - 11.5) * 88; q = P(x, FY - 10 + 12 * math.sin(i * 1.1) * math.cos(j_ * 0.9), z)
            if np.linalg.norm(q) < 1102: fill(w, q, UP, Z, (82, 12, 82), W.BLUE if (3 * i + 5 * j_) % 17 == 0 else CIGAR if j_ in (4,) else PROP if (i // 2 + j_) % 3 else RAIL, "it was a field near Glasgow and it was raining", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and the ordinary one went underneath with the coal", "it had got a propeller on the front and one on the back", "everybody came and had a go and they said marvellous")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "train": eye([0, 80, -1950], [0, 20, 0], 84),
    "coal": eye([500, -250, -1850], [80, -640, -560], 48),
    "propeller": eye([1550, 300, -1100], [500, 60, 0], 56),
}
PARTS = {"nucleus": "Lightship", "membrane": "Icicles", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Greyhound", "Time", 4), ("Harvestman", "Mass", 4), ("Squirrel", "Space", 2), ("WeaverBird", "Charge", 4), ("Silverfish", "Time", 5))]
HIVES = []
