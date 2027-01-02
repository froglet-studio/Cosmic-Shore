"""It is a box and it can count.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hewasnineteenandhisfatherhadgotinkonhiscuffs"
SEED = 3687
NAME = "You Turn This One and That One Turns All by Itself"
DESCRIPTION = "His father did the taxes, and it was for the whole of the north, and it was all in pounds and bits of pounds, and there were twenty of these in one of those. And he did it every night with a candle. And he was so tired that he had written the same line three times. And his boy was nineteen, and he was not very well, and he used to sit there and watch him. And he said, papa, a wheel could do that. And his father said, go to bed. And he made one. And it did not work. And he made one out of brass, and one out of ivory, and he made fifty. And the hard bit was the carrying. Because when this one gets to nine, and you go one more, it has to say nothing at all and it has to give the next one a push. And he did it with a little arm, and it climbed up all the way from nothing to nine, and then it fell off. And that was the push. And there was one that said nine nine nine nine nine nine. And his father put in one. And it went clack, and clack, and it went all the way along, like a row of people being told something. And then it was all noughts, with a one at the front. And his father put his pen down. And a clerk said that it would be the end of clerks. And it cost as much as a horse, and you could not take away with it, not really."
SUBJECT = "Blaise Pascal's adding machine, the Pascaline, built in Rouen from 1642 to help his tax collector father, with numbered wheels and a falling weight that carries the ten."
ORIGIN = {
    "maker": "a boy who used to sit there and watch",
    "today": "it has just gone clack all the way along",
    "needs": "something to take away with",
}
BRASS, WHEELS, FATHER = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # a box that can count: the lid of it stands up behind the core, with a row of little windows, and they say one and then all noughts
    for i in range(-9, 10):
        for j in range(-5, 8):
            x, y = 98 * i, 96 * j + 40; p = P(x, y, 560 - 0.00026 * (x * x + y * y)); rim = abs(i) == 9 or j in (-5, 7)
            if abs(i) < 9 and j in (4, 5): continue
            (fill(w, p, W.unit(P(-0.0004 * x, -0.0004 * y, -1)), UP, (94, 30 if rim else 10, 92), W.BLUE if rim and (i + j) % 2 else BRASS if rim or (i + j) % 7 else FATHER, "it was made of brass and there were fifty of them", 446, 1130) if 500 < np.linalg.norm(p) < 1096 else None)
    G = {"1": ("010", "110", "010", "010", "111"), "0": ("111", "101", "101", "101", "111")}
    for n, ch in enumerate("100000"):
        cx = -600 + 240 * n
        for r in range(5):
            for c in range(3):
                x, y = cx + 50 * (c - 1), 584 - 46 * r; p = P(x, y, 470 - 0.00026 * (x * x + y * y)); on = G[ch][r][c] == "1"; (fill(w, p, -Z, UP, (47, 24, 43), W.BLUE if on else FATHER, "and then it was all noughts with a one at the front", 446, 1130) if np.linalg.norm(p) < 1110 else None)
        [fill(w, P(cx + 120, 500, 480 - 0.00026 * cx * cx), -Z, UP, (34, 34, 236), BRASS, "and then it was all noughts with a one at the front", 446, 1130) if n < 5 else None]
    # you turn this one, and that one turns all by itself: six wheels along the front with spokes in, going round the core like a smile
    def wheel(c, n_, R, D_, part, sp, teeth=0, th=26):
        a1, a2 = W.tangent_pair(n_); k = round(math.tau * R / 62)
        for z_ in range(k): q = math.tau * z_ / k; o = a1 * math.cos(q) + a2 * math.sin(q); t = a2 * math.cos(q) - a1 * math.sin(q); p = c + o * R; (fill(w, p, n_, t, (44, th, math.tau * R / k * 0.92), W.BLUE if z_ % 5 == 0 else D_, part, 446, 1130) if 480 < np.linalg.norm(p) < 1100 else None); (fill(w, p + o * 46, n_, o, (30, th, 42), D_, part, 446, 1130) if teeth and z_ % 2 and 480 < np.linalg.norm(p + o * 46) < 1100 else None)
        for z_ in range(sp): q = math.tau * z_ / sp; o = a1 * math.cos(q) + a2 * math.sin(q); m_ = max(1, int((R - 50) / 62)); [(fill(w, c + o * (34 + (R - 60) * (m + 0.5) / m_), n_, o, (17, 15, (R - 60) / m_ * 0.92), W.BLUE if m == m_ - 1 else D_, part, 446, 1130) if 480 < np.linalg.norm(c + o * (34 + (R - 60) * (m + 0.5) / m_)) < 1100 else None) for m in range(m_)]
        fill(w, c, n_, a1, (46, th + 14, 46), W.BLUE, part, 446, 1130) if 480 < np.linalg.norm(c) < 1100 else None
    for n in range(6): x = -625 + 250 * n; c = P(x, -560 + 0.00042 * x * x, -470 + 0.00020 * x * x); wheel(c, W.unit(P(-0.0003 * x, 0.62, -0.8)), 104, WHEELS, "you turn this one and that one turns all by itself", 10)
    # and inside it, the big ones, on both sides, with a little arm that climbs up and then falls off
    for e in (-1, 1):
        wheel(P(790 * e, 60, -60), W.unit(P(-0.72 * e, 0, -0.69)), 270, WHEELS if e < 0 else BRASS, "a wheel could do that", 8, 1, 34); wheel(P(720 * e, 440, -330), W.unit(P(-0.6 * e, -0.2, -0.77)), 128, FATHER, "a wheel could do that", 6, 1, 26); wheel(P(810 * e, -330, -260), W.unit(P(-0.7 * e, 0.2, -0.68)), 104, BRASS if e < 0 else WHEELS, "a wheel could do that", 6, 1, 26)
    a_ = P(-330, 800, -250); tube(w, [a_, a_ + P(170, 70, -30), a_ + P(330, 20, -60), a_ + P(400, -110, -60)], [22, 24, 24, 30], WHEELS, "with a little arm that climbed up and then it fell off", 7, 40, lambda t, k: W.BLUE if t > 0.85 else WHEELS)
    # his father, with a candle, and ink on his cuffs, and the boy who sat there
    b = P(-250, -840, -600); f = W.unit(P(0.5, 0, 0.8)); sit(w, b, f, FATHER, 1.7, ((1.2, 1.3), (1.3, 1.0)), "his father had got ink on his cuffs"); hd(b + UP * 244, 60, f, W.BLUE, WHEELS, "his father had got ink on his cuffs"); b = P(170, -840, -600); f = W.unit(P(-0.5, 0, 0.8)); sit(w, b, f, WHEELS, 1.35, ((1.6, 1.2), (0.8, 0.9)), "and his boy used to sit there"); hd(b + UP * 196, 50, f, W.BLUE, FATHER, "and his boy used to sit there")
    cd = P(-40, -800, -640); [fill(w, cd + UP * 38 * m + P(math.cos(q), 0, math.sin(q)) * 20, P(math.cos(q), 0, math.sin(q)), UP, (24, 9, 35), W.BLUE, "he did it every night with a candle", 446, 1130) for m in range(4) for q in [math.tau * z_ / 5 for z_ in range(5)]]; ball(cd + UP * 176, 26, BRASS, "he did it every night with a candle", 19, 11)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and then it was all noughts with a one at the front", "with a little arm that climbed up and then it fell off", "his father had got ink on his cuffs", "he did it every night with a candle")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "box": eye([0, 40, -2050], [0, 0, 0], 86),
    "father": eye([-60, -300, -1750], [-60, -560, -300], 58),
    "side": eye([1100, 700, -1200], [0, 0, 0], 78),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Cartwheels", "cytoplasm": ("Pip", "even"), "sky": "Attic"}
FLORA = [
    {"species": "PaperLantern", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "MorningGlory", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Caligo", "Charge", 4), ("SeaAngel", "Time", 4), ("Flittermouse", "Space", 3), ("Acherontia", "Mass", 4), ("Nightjar", "Space", 3))]
HIVES = []
