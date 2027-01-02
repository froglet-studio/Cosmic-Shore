"""Open wide. Good girl. Down it goes.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "thecowhadamagnetinhertummyandshewasveryproud"
SEED = 4347
NAME = "She Had Eaten a Gate and You Would Not Have Known"
DESCRIPTION = "And a cow does not look at her dinner. She just gets all of it. And there might be a nail in it, and there might be a bit of a fence. And it is not like when you do it, because it does not come out, it stays in the second one, and she has got four. And it sits next to her heart and it pokes. And so when she is one the farmer comes with a magnet! And it is as big as my finger and it is smooth. And he puts his arm in up to there. And she swallows it, and she looks a bit surprised. And it goes down in the second one and it stays there for all of her life. And every nail goes to it and hangs on. And it all stays in a ball and it does not poke her. And if you want to know if she has had hers you hold a compass by her. And it goes round and it points at the cow! And there was one who had got a whole hedgehog of them in there, nails and staples and a key and the end of a gate. And she had been eating very well. And I stood next to her and my zip went a bit funny. But that might have been me."
SUBJECT = "Cow magnet swallowed by cattle to hold nails and wire in the reticulum, hardware disease, a compass finds it"
ORIGIN = {
    "maker": "a farmer with a very long arm",
    "today": "nails and staples and a key",
    "needs": "somebody who does not look at her dinner",
}
COW, NAIL, MAG = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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

    def spin(c, prof, part, col, s=60, th=13, a0=0.0, a1=math.tau, ax=UP, sx=X):          # a pot, a bell or a skirt, turned on a wheel; the colour None leaves a gap; -90 degrees is the front
        c = np.array(c, float); ax = W.unit(np.array(ax, float)); sx = W.unit(np.array(sx, float) - ax * (np.array(sx, float) @ ax)); sz = np.cross(sx, ax)
        for m in range(len(prof) - 1):
            (y0, r0), (y1, r1) = prof[m], prof[m + 1]; L = math.hypot(y1 - y0, r1 - r0); nn = max(1, round(L / s))
            for v in range(nn):
                t = (v + 0.5) / nn; y = y0 + (y1 - y0) * t; r = r0 + (r1 - r0) * t; k = max(3, round(r * (a1 - a0) / s))
                for i in range(k):
                    a = a0 + (a1 - a0) * (i + 0.5) / k; C = col(m, a, i)
                    if C is None: continue
                    o = sx * math.cos(a) + sz * math.sin(a); fill(w, c + o * r + ax * y, W.unit(o * (y1 - y0) - ax * (r1 - r0)), (o * (r1 - r0) + ax * (y1 - y0)) / L, (r * (a1 - a0) / k * 0.92, th, L / nn * 0.93), C, part, 446, 1130)
    # that is what is in there, and the core is the magnet and it is all hanging on, and it is like a hedgehog
    FY = -800; PN = "those are the nails and there is a whole hedgehog of them"; PK = "and that is a key"; PG = "and that is the end of the gate"; PS = "and those are staples"
    n = 46
    for g in range(n):
        y = 1 - 2 * (g + 0.5) / n; r = math.sqrt(1 - y * y); a = g * 2.39996; d = P(math.cos(a) * r, y, math.sin(a) * r)
        if d[1] < -0.62 or (abs(d[0]) < 0.3 and d[2] < -0.75): continue
        t = g % 5; s_ = W.unit(np.cross(d, UP + P(0.01, 0, 0.1))); u_ = np.cross(d, s_); L = 330 + 60 * (g % 3)
        if t in (0, 1, 3): rod(d * 480, d * (480 + L), 26, NAIL if t else MAG, PN, 66, 5); disc(d * (500 + L), d, 62, W.BLUE if t == 1 else NAIL, PN, 34, 15)
        elif t == 2: [rod(d * 480 + s_ * e * 52, d * 740 + s_ * e * 52, 18, COW, PS, 62) for e in (-1, 1)]; rod(d * 752 - s_ * 60, d * 752 + s_ * 60, 20, W.BLUE, PS, 40)
        else: rod(d * 480, d * 760, 27, MAG, PK, 60, 5); [fill(w, d * 850 + (s_ * math.cos(b) + d * math.sin(b)) * 74, s_ * math.cos(b) + d * math.sin(b), d * math.cos(b) - s_ * math.sin(b), (32, 26, 50), W.BLUE if m == 0 else MAG, PK, 446, 1130) for m in range(8) for b in [math.tau * m / 8]]; [fill(w, d * (520 + 60 * m) + s_ * 58, u_, s_, (40, 24, 60), MAG, PK, 446, 1130) for m in range(2)]
    # that is her and she looks a bit surprised, and that is the farmer and he has got his arm in
    PC = "that is her and she looks a bit surprised"; c = P(-160, FY + 14, -700); f = W.unit(P(0.95, 0, -0.3)); s_ = np.cross(UP, f); rows(c + UP * 210, P(100, 180, 104), 42, 13, PC, lambda q, r, i: W.BLUE if (r * 3 + i * 5) % 7 < 2 else COW, lambda q: True, f, s_); [rod(c + f * u * 120 + s_ * v * 52, c + f * u * 120 + s_ * v * 52 + UP * 118, 27, COW, PC, 42) for u in (-1, 1) for v in (-1, 1)]; h = c + f * 236 + UP * 290; ball(h, P(62, 74, 62), COW, PC, 30, 12, None, None); ball(h + f * 62 - UP * 40, P(46, 40, 46), W.BLUE, PC, 25, 12, None, None); [fill(w, h + s_ * e * 90 + UP * 30, UP, W.unit(s_ * e - UP * 0.3), (40, 13, 64), COW, PC, 446, 1130) for e in (-1, 1)]; [rod(h + UP * 66 + s_ * e * 34, h + UP * 120 + s_ * e * 64, 15, NAIL, PC, 34) for e in (-1, 1)]
    PF = "that is the farmer and that is hers in his hand"; c = P(330, FY + 14, -690); f = W.unit(P(-1, 0, -0.1)); man(w, c, UP, f, MAG, 1.9, ((0.9, 1.3), (0.2, 0.2)), 0.0, part=PF); hd(c + UP * 372, 54, f, W.BLUE, NAIL, PF); disc(c + UP * 424, UP, 84, NAIL, PF, 40, 12); spin(c + f * 176 + UP * 270 - Z * 20, [(0, 22), (90, 22)], "and that is the magnet and it is as big as my finger", lambda m, a, i: MAG if i % 2 else W.BLUE, 30, 13)
    PQ = "and that is the compass and it is pointing at the cow"; c = P(90, FY + 40, -800); disc(c, W.unit(P(0, 1, -0.5)), 74, W.BLUE, PQ, 36, 14); fill(w, c + W.unit(P(0, 1, -0.5)) * 24, W.unit(P(0, 1, -0.5)), W.unit(P(-1, 0.1, 0.2)), (24, 12, 110), MAG, PQ, 446, 1130)
    PO = "those are the other ones and they have all got one"
    for g in range(8): a = math.radians(4 + 24.5 * g); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-o[2], 0, o[0]); c = o * 810 + UP * (FY + 180); C = (COW, NAIL, MAG)[g % 3]; rows(c, P(78, 142, 82), 40, 13, PO, lambda q, r, i, g=g, C=C: W.BLUE if (r * 3 + i * 5 + g) % 7 < 2 else C, lambda q: True, s_, UP); h = c + s_ * 176 + UP * 56; ball(h, P(48, 54, 48), C, PO, 26, 12, None, None); [rod(c + s_ * u * 86 + UP * -76, c + s_ * u * 86 - UP * 162, 24, C, PO, 40) for u in (-1, 1)]

    floors.lay(w, "plots", FY - 6, "and that is the farm yard", NAIL, COW)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the magnet and it is as big as my finger", "and that is the compass and it is pointing at the cow", "and that is a key", "and those are staples", "that is her and she looks a bit surprised", "that is the farmer and that is hers in his hand")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hedgehog": eye([-60, 160, -1950], [0, 60, 0], 98),
    "cow": eye([0, -330, -1850], [20, -540, -690], 58),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Molecule", "membrane": "Compasses", "cytoplasm": ("Key", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Daffodil", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SwordBill", "Charge", 4), ("StagBeetle", "Mass", 4), ("Meleagris", "Space", 4), ("OrchidMantis", "Time", 4), ("Triturus", "Space", 4))]
HIVES = []
