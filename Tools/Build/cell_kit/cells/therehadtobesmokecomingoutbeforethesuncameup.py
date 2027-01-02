"""Smoke! I can see smoke. It is ours. Quick, throw the axe.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "therehadtobesmokecomingoutbeforethesuncameup"
SEED = 4075
NAME = "It Took One Night and the Door Was Off Another House"
DESCRIPTION = "It is a house and it is not finished, and it is the middle of the night, and everybody is helping. And it was in Wales, and people said that if you could build a house in one night, on a bit of ground that was nobody's, then it was yours for ever. But there had to be smoke coming out of the chimney before the sun came up. And so they got it all ready in secret, behind a hedge, the door and the window and the chimney. And then it was dark, and it was the shortest night because that is the only one that is dry, and they all came, all the uncles, with lanterns. And they made it out of turf, like cake. And one aunty only did the fire. And the sun was coming. And there was some smoke. And then he stood in the doorway and he threw his axe as far as he could, and that is how big the garden was. And his brother was a better thrower, and so they let his brother do it. And the next year you could make it out of stones, on the outside, and take the turf out through the window."
SUBJECT = "Ty unnos, Welsh one-night house, squatter's right on common land, throwing the axe"
ORIGIN = {
    "maker": "the hedge, they have hidden the chimney behind it",
    "today": "is it up, is it lit, is it morning, not yet, QUICK",
    "needs": "a longer night, or a smaller house",
}
TURF, NIGHT, FIRE = W.TEAMS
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
    # that is the house, it is only half done, it is all turf, and the core is in it, it is the fire, and the smoke is coming out
    PH = "it is all turf and they have only got one night"; FY = -800
    for (ax, s_) in ((0, -1), (0, 1), (2, 1), (2, -1)):
        for i in range(13):
            for r in range(11):
                u_ = (i - 6) * 92 + 46 * (r % 2); y = FY + 60 + 88 * r; q = P(s_ * 620, y, u_) if ax == 0 else P(u_, y, s_ * 600)
                if abs(u_) > 600 or r > 7 + 3 * math.sin(i * 0.9 + 2 * s_ + ax): continue
                if ax == 2 and s_ < 0 and abs(u_) < 430 and r > 1: continue
                if ax == 0 and abs(u_) < 100 and r in (5, 6): continue
                fill(w, q, P(s_, 0, 0) if ax == 0 else P(0, 0, s_), Z if ax == 0 else X, (82, 10, 84), W.BLUE if (2 * i + 3 * r) % 13 == 0 else TURF, PH, 446, 1130) if 505 < np.linalg.norm(q) < 1085 else None
    for e in (-1, 1):
        for i in range(6): [fill(w, q, W.unit(P(e * 0.6, 0.8, 0)), W.unit(P(e * 0.8, -0.6, 0)), (66, 26, 300), W.BLUE if i == 2 else NIGHT, "those are the sticks for the roof and two of them are on", 446, 1130) for q in [P(e * 420, 500, -560 + 225 * i), P(e * 180, 690, -560 + 225 * i)] if 520 < np.linalg.norm(q) < 1060 and not (e > 0 and i in (1, 3))]
    # that is the chimney and that is the smoke, it is the smoke that counts
    PS = "that is the smoke and it has to come out before the sun"
    for m in range(4): [fill(w, P(360 + 62 * dx, 590 + 74 * m, 330 + 62 * dz), P(dx, 0, dz), UP, (112, 18, 70), W.BLUE if m == 3 else TURF, "that is the chimney and it was behind the hedge", 446, 1130) for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)) if np.linalg.norm(P(360 + 62 * dx, 590 + 74 * m, 330 + 62 * dz)) < 1080]
    pts = [P(330, 850, 220), P(230, 900, 60), P(60, 940, -90), P(-160, 900, -200), P(-380, 860, -190), P(-560, 760, -60)]; tube(w, pts, [40, 58, 76, 90, 82, 50], FIRE, PS, 9, 62, lambda t, k: W.BLUE if k % 3 == 0 else FIRE, th=11)
    # those are the uncles, they have got lanterns and bits of turf, and that is him, he is throwing the axe
    PA = "that is his brother and he throws further"; c = P(-320, FY + 16, -750); f = W.unit(P(0.3, 0, -1)); man(w, c, W.unit(UP - f * 0.2), f, FIRE, 1.8, ((-0.5, 2.0), (0.9, 1.6)), 0.5, part=PA); hd(c + W.unit(UP - f * 0.2) * 353, 49, f, W.BLUE, NIGHT, PA, False); o = P(140, -130, -860); d = W.unit(P(0.7, 0.5, -0.1)); [fill(w, o + d * (g - 2) * 56, -Z, d, (18, 18, 52), TURF, "that is the axe and it is where the garden goes to", 446, 1130) for g in range(5)]; [fill(w, o + d * 100 + W.unit(P(0.5, -0.7, 0)) * (24 + 34 * g), -Z, d, (34, 14, 62 + 26 * g), W.BLUE if g else FIRE, "that is the axe and it is where the garden goes to", 446, 1130) for g in range(2)]
    PU = "those are all the uncles and they have got lanterns"
    for i in range(13):
        a = math.radians(-60 + 24 * i + (12 if i > 5 else 0)); R = 850; c = P(math.cos(a) * R, FY + 14, math.sin(a) * R); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); s = P(-f[2], 0, f[0]); C = (NIGHT, FIRE)[i % 2]; man(w, c, UP, f, C, 1.4, ((0.9, 1.4), (0.4, 1.9)), 0.25, part=PU); hd(c + UP * 274, 38, f, W.BLUE, (TURF, NIGHT)[i % 2], PU, i % 4 == 3); o = c + UP * 175 + f * 120 - s * 60; ball(o, P(30, 36, 30), FIRE if C is NIGHT else TURF, PU, 12, 11, lambda d: W.BLUE if d[1] > 0.6 else FIRE)

    floors.lay(w, "lattice", FY - 6, "that is the common and it is nobody's until the morning", FIRE, NIGHT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it is all turf and they have only got one night", "that is the smoke and it has to come out before the sun", "that is his brother and he throws further")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "house": eye([-60, 160, -1950], [0, 40, 0], 86),
    "smoke": eye([700, 1050, -1350], [50, 760, 60], 52),
    "axe": eye([-350, -200, -1950], [-100, -450, -780], 46),
}
PARTS = {"nucleus": "Campfires", "membrane": "Gaslights", "cytoplasm": ("Ash", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Raccoon", "Mass", 2), ("Zeus", "Time", 4), ("BarnOwl", "Space", 4), ("Squirrel", "Space", 2), ("Vipera", "Charge", 4))]
HIVES = []
