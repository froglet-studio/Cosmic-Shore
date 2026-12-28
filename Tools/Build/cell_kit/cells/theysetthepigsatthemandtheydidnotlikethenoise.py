"""Run. No, do not run, they do not like it if you run.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theysetthepigsatthemandtheydidnotlikethenoise"
SEED = 3959
NAME = "They Were as Big as a House and They Did Not Like the Pigs"
DESCRIPTION = "It is some elephants and they are all going backwards. And there was a town, and a king had come with his army to knock it down, and he had got elephants, and they had towers on with men in. And nobody could stop them. And somebody in the town said, well, they do not like pigs. And so they got all of the pigs, and they opened the gate, and they let them out, and they were all squealing. And the elephants put their ears out. And then they turned round, and they went straight back over the top of their own army. And after that the king said that every baby elephant had to grow up with a pig, so that it would get used to it. And I bet they were friends."
SUBJECT = "War pigs at the siege of Megara, 266 BC, Antigonus Gonatas, war elephants panicked by squealing pigs, Polyaenus"
ORIGIN = {
    "maker": "an elephant, it wants to go home",
    "today": "what is that noise, what is that NOISE",
    "needs": "a bucket of apples, and some for the pig",
}
GREY, TOWER, PIG = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # it is an elephant and it is looking right at you, and the core is its forehead, and its ears have gone out
    PE = "they were as big as a house and they had men on the top"; FY = -800
    for e in (-1, 1):
        for i in range(9):
            for j_ in range(13):
                t = i / 8; an = math.radians(74 - 11.4 * j_); R = 505 + 62 * i; top = 1.0 - 0.5 * (t ** 2) * (1 if j_ > 8 else 0.35)
                q = P(e * math.cos(an) * R * 1.02, math.sin(an) * R * 0.94 + 60, -60 + 150 * math.sin(t * 2.6) - 60 * t + 26 * math.sin(j_ * 1.1))
                if np.linalg.norm(q) < 470 or np.linalg.norm(q) > 1090 or (j_ > 10 and i > 14 - j_): continue
                fill(w, q, W.unit(P(0.42 * math.cos(t * 2.6) * e, 0.22 * math.cos(j_ * 1.1), -1)), W.unit(P(e * math.cos(an), math.sin(an), 0)), (math.radians(11.4) * R * 0.90, 13, 57), W.BLUE if (3 * i + 2 * j_) % 13 == 0 else PIG if i == 8 else GREY, "it put its ears out and it went backwards", 446, 1130)
    tube(w, [P(0, -300, -400), P(0, -430, -520), P(-20, -560, -620), P(-90, -610, -760), P(-210, -560, -830), P(-270, -440, -800), P(-230, -350, -760)], [150, 130, 108, 88, 70, 56, 48], GREY, PE, 13, 50, lambda t, k: W.BLUE if k % 6 == 5 else GREY)
    for e in (-1, 1):
        tube(w, [P(e * 230, -330, -370), P(e * 300, -470, -520), P(e * 330, -500, -680), P(e * 300, -430, -790)], [58, 50, 36, 20], TOWER, PE, 9, 46, lambda t, k: W.BLUE if k % 2 else TOWER)
        ball(P(e * 300, 40, -470), P(46, 52, 34), TOWER, PE, 26, 14); ball(P(e * 312, 40, -512), P(20, 24, 18), PIG, PE, 18, 13); [fill(w, P(e * (300 + 30 * m), 110 - 12 * abs(m), -472), W.unit(P(0.4 * e, 0.3, -1)), X, (28, 17, 36), GREY, PE, 446, 1130) for m in (-1, 0, 1)]
        tube(w, [P(e * 260, -440, 60), P(e * 280, -620, 60), P(e * 280, -790, 60)], [140, 124, 134], GREY, PE, 13, 62, lambda t, k: W.BLUE if k % 5 == 4 else GREY)
    # that is the tower, it is on its head, it is tied on, and there are men in it with spears
    for m in range(4):
        for (n_, s_) in ((Z, X), (-Z, X), (X, Z), (-X, Z)):
            for i in range(5): q = P(0, 520 + 82 * m, 120) + n_ * (205 - 8 * m) + s_ * (i - 2) * 80; (fill(w, q, n_, UP, (75, 17, 77), W.BLUE if (i + 2 * m) % 5 == 0 else PIG if m == 1 else TOWER, "there was a tower on the top with a flag", 446, 1130) if (m < 3 or i % 2 == 0) and np.linalg.norm(q) < 1095 else None)
    for i in range(4): c = P((i - 1.5) * 96, 770, 90 + 60 * (i % 2)); hd(c, 40, -Z, W.BLUE, GREY, "there was a tower on the top with a flag", False); rod(c + P(50, -40, -40), c + P(90, 150, -80), 15, PIG, "there was a tower on the top with a flag", 46)
    # and there are the pigs, there are ever so many, and they are all squealing
    k_ = 0
    for r in range(4):
        for i in range(5 + r):
            x = (i - (4 + r) / 2) * 176 + 30 * math.sin(r * 2); z = -430 - 128 * r; k_ += 1; c = P(x, FY + 74 + 24 * (k_ % 3 == 0), z); f = W.unit(P(-x * 0.0006 + 0.2 * math.sin(k_ * 2), 0, 1))
            if np.linalg.norm(c) > 1075 or (abs(x + 200) < 120 and z < -700): continue
            s_ = P(f[2], 0, -f[0]); ball(c, P(48, 44, 66), PIG, "it was all of the pigs and they were all squealing", 27, 13, lambda q: W.BLUE if q[1] > 0.75 else PIG); h = c + f * 78 + UP * 16; ball(h, P(32, 32, 28), PIG, "it was all of the pigs and they were all squealing", 23, 13); fill(w, h + f * 36, f, UP, (26, 21, 30), W.BLUE, "it was all of the pigs and they were all squealing", 446, 1130); [fill(w, h + s_ * e * 24 + UP * 36, W.unit(f + UP * 0.2), W.unit(UP + s_ * e * 0.5), (22, 14, 30), TOWER, "it was all of the pigs and they were all squealing", 446, 1130) for e in (-1, 1)]; [rod(c + s_ * e * 26 + f * g * 34 - UP * 30, c + s_ * e * 26 + f * (g * 34 + 20 * (-1) ** k_) - UP * 80, 17, PIG, "it was all of the pigs and they were all squealing", 40) for e in (-1, 1) for g in (-1, 1)]; [fill(w, c - f * (72 + 12 * g) + UP * (20 + 14 * g), W.unit(s_), W.unit(UP + f * (0.7 * (-1) ** g)), (13, 13, 20), W.BLUE, "it was all of the pigs and they were all squealing", 446, 1130) for g in range(3)]
    # that is their own army, and they went over the top of it
    for i in range(15):
        a = math.radians(8 + 164 * i / 14); R = 640 + 130 * (i % 3); c = P(math.cos(a) * R, FY + 26, math.sin(a) * R)
        if np.linalg.norm(c) > 1060: continue
        d = P(math.cos(a), 0, math.sin(a)); T = P(-math.sin(a), 0, math.cos(a))
        if i % 3 == 1: man(w, c + UP * 14, T, UP, TOWER, 1.15, ((0.5, 2.7), (0.6, 2.6)), 0.5, part="they went straight over the top of their own army"); hd(c + T * 226 + UP * 14, 38, UP, W.BLUE, GREY, "they went straight over the top of their own army", False)
        else: u = W.unit(UP + d * 0.3); man(w, c, u, d, TOWER, 1.2, ((0.5, 2.8), (0.6, 2.7)), 0.8, part="they went straight over the top of their own army"); hd(c + u * 235, 39, d, W.BLUE, GREY, "they went straight over the top of their own army", False)
        disc(c + T * 84 + UP * 90, W.unit(d + UP * 0.3), 62, PIG, "they went straight over the top of their own army", 34, 14, lambda t: W.BLUE if t < 0.4 else TOWER)
    for r in range(11): R = 50 + 86 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, W.unit(P(0.1 * math.sin(n * 2.1), 1, 0.1 * math.cos(n * 1.7 + r))), P(-math.sin(a), 0, math.cos(a)), (80, 11, math.tau * R / k * 0.9), W.BLUE if (n * 2 + r) % 9 == 0 else TOWER if (n + r) % 3 else GREY, "it was outside the town and it was all dust", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY + 8 * math.sin(n * 2.7 + r), math.sin(a) * R)] if np.linalg.norm(q) < 1108]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was all of the pigs and they were all squealing", "there was a tower on the top with a flag", "they went straight over the top of their own army")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "elephant": eye([200, 200, -1950], [0, -40, 0], 70),
    "pigs": eye([500, -250, -1800], [0, -680, -600], 46),
    "side": eye([1500, 500, -1100], [0, -60, 0], 58),
}
PARTS = {"nucleus": "Meander", "membrane": "Kites", "cytoplasm": ("Grain", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triturus", "Space", 4), ("Argyroneta", "Charge", 4), ("Gerris", "Time", 4), ("Earwig", "Mass", 4), ("Gallus", "Time", 4))]
HIVES = []
