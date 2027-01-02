"""Do not tell it. Lift with your knees. Turn it right round.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "theyturnedthesunflowerroundinthenightforajoke"
SEED = 4346
NAME = "It Had Got Up Early and It Was Looking at the Shed"
DESCRIPTION = "And all day long it looks at the sun. And in the evening its neck is bent right over that way. And then it is dark, and there is nobody looking. And it turns itself back again! All by itself in the dark. And in the morning it is facing the right way before he has even come up. And so how does it know. And they went out with a torch and they turned the pot round. And they tip toed. And in the morning the sun came up, and it was looking at the shed. And all the other ones were going, there he is, there he is. And it was so embarrassed. And it took it days. And it did not get as big as the others because it was always late. And it is a clock, and it is in its neck, and one side grows in the day and the other side grows in the night. And then when it is grown up it stops. And it looks at the morning for ever after and it does not turn round for anybody. And that makes it warm, and the bees come to the warm ones first. And they turned some of those round as well, and the bees went to next door."
SUBJECT = "Sunflowers follow the sun with a circadian clock and turn back at night, pots rotated, California 2016, bees prefer east facing flowers"
ORIGIN = {
    "maker": "a torch and some people on tip toe",
    "today": "a pot that turns",
    "needs": "somebody up there who comes up every day",
}
PETAL, LEAFC, POT = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # that is the sun and he has just come up, and the core is him, and they are all looking at him and there is one that is not
    FY = -800; PR = "and those are his rays and he has only just got up"
    for g in range(24):
        a = math.tau * g / 24; d = P(math.cos(a), math.sin(a), 0); n = 3 if g % 2 else 2; [fill(w, d * (500 + 74 * m), P(0, 0, -1), d, (70 - 20 * m, 18, 70), W.BLUE if m == 0 and g % 2 == 0 else PETAL, PR, 446, 1130) for m in range(n) if math.sin(a) > -0.9]
    def flower(c, f, R, C, Q, n=11):
        f = W.unit(f); u_ = W.unit(np.cross(f, Z if abs(f[2]) < 0.8 else UP)); v_ = np.cross(f, u_); disc(c, f, R * 0.52, POT, Q, 34, 24, lambda t: W.BLUE if t > 0.7 else POT); [fill(w, c + (u_ * math.cos(b) + v_ * math.sin(b)) * R * 0.92 + f * 8, W.unit(f - (u_ * math.cos(b) + v_ * math.sin(b)) * 0.3), u_ * math.cos(b) + v_ * math.sin(b), (R * 0.42, 14, R * 0.66), C, Q, 446, 1130) for m in range(n) for b in [math.tau * m / n]]
    PA = "those are the ones who are looking at him"; PS = "and those are their necks"
    for g in range(9):
        a = math.radians(-24 + 28.5 * g); o = P(math.cos(a), math.sin(a), 0); c = o * 905 + Z * 40
        if g == 4: continue
        f = W.unit(-o * 0.8 - Z * 0.75); flower(c, f, 128, PETAL, PA); e = 1 if o[0] > 0 else -1; b = P(e * min(980, abs(c[0]) + 90), c[1] - 210, 110); pts = [c - f * 40, c - f * 120 + UP * 20, b]; tube(w, [p for p in pts if np.linalg.norm(p) < 1080] if sum(np.linalg.norm(p) < 1080 for p in pts) > 1 else [c - f * 40, c - f * 90], [20, 20, 18][:max(2, sum(np.linalg.norm(p) < 1080 for p in pts))], LEAFC, PS, 6, 52)
    # that is the one that they turned round and it is looking at the shed
    PJ = "that is the one that they turned round and it is looking at the shed"; c = P(0, FY + 14, -700); spin(c, [(0, 96), (130, 134), (160, 146)], "that is the pot and that is where they had hold of it", lambda m, a, i: W.BLUE if m == 1 and i % 2 else POT, 44, 14); tube(w, [c + UP * 150, c + UP * 270 + Z * 10, c + UP * 380 - Z * 30, c + UP * 400 - Z * 90], [24, 22, 20, 18], LEAFC, PJ, 7, 46); flower(c + UP * 390 - Z * 130, P(0.1, -0.25, -1), 150, PETAL, PJ, 13); [fill(w, c + UP * (230 + 40 * m) + X * e * (74 + 50 * m), W.unit(UP - Z * 0.4), W.unit(P(e, 0.35, 0)), (70 - 20 * m, 12, 84), LEAFC, PJ, 446, 1130) for e in (-1, 1) for m in range(2)]
    # those are the ones on tip toe and they are laughing
    for Q, x, z, sg, C in (("that is the one with the torch", -330, -660, 1, POT), ("and that is the one who is saying ssh", 340, -660, -1, LEAFC)): c = P(x, FY + 14, z); f = W.unit(P(sg, 0, -0.4)); man(w, c, W.unit(UP + f * 0.15), f, C, 1.8, ((0.8, 1.3), (0.7, 1.0)), 0.5, part=Q); hd(c + UP * 350 + f * 50, 52, f, W.BLUE, PETAL, Q)
    c = P(-190, FY + 250, -690); rod(c, c + P(60, -14, 0), 24, POT, "and that is the torch", 34); [fill(w, c + P(100 + 46 * m, -24 - 12 * m, 0), UP, X, (34 + 24 * m, 14, 42), W.BLUE, "and that is the torch", 446, 1130) for m in range(2)]
    PH = "that is the shed and it does not know what to do"; PO = "and those are the ones who were late"
    for g in range(9):
        a = math.radians(0 + 22.5 * g); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-o[2], 0, o[0]); c = o * 800 + UP * (FY + 14)
        if g == 4: [fill(w, c + s_ * (-105 + 70 * i) + UP * (40 + 74 * m), -o, UP, (66, 18, 71), W.BLUE if i in (1, 2) and m < 3 else POT, PH, 446, 1130) for i in range(4) for m in range(5)]; [fill(w, c + s_ * e * 74 + UP * 426, W.unit(-o * 0.3 + UP + s_ * e * 0.6), s_, (120, 18, 150), LEAFC, PH, 446, 1130) for e in (-1, 1)]
        else: H = 200 + 40 * (g % 3); rod(c, c + UP * H, 17, LEAFC, PO, 50); flower(c + UP * (H + 40) - o * 30, -o + UP * 0.3, 92, PETAL, PO, 9); [fill(w, c + s_ * e * 60 + UP * 100, W.unit(UP - o * 0.4), W.unit(s_ * e + UP * 0.4), (52, 12, 88), LEAFC, PO, 446, 1130) for e in (-1, 1)]

    floors.lay(w, "scales", FY - 6, "and that is the garden path", LEAFC, POT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the one that they turned round and it is looking at the shed", "and that is the torch", "that is the pot and that is where they had hold of it", "that is the one with the torch", "and that is the one who is saying ssh")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "sun": eye([-60, 160, -1950], [0, 60, 0], 98),
    "pot": eye([0, -330, -1850], [0, -520, -700], 58),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Druse", "membrane": "Gaslights", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "DevilsClaw", "element": "Charge", "count": 3, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Orycteropus", "Charge", 4), ("Bathypterois", "Time", 4), ("Myrmeleon", "Time", 4), ("VampireSquid", "Time", 4), ("Monitor", "Space", 4))]
HIVES = []
