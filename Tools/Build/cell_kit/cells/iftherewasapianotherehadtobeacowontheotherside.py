"""One cow, please. Oh. And two calves. I see.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "iftherewasapianotherehadtobeacowontheotherside"
SEED = 4004
NAME = "If You Had a Piano You Had to Have a Cow"
DESCRIPTION = "It is a train and it has only got one rail, and it goes in the middle, and the train sits on it like bags on a donkey. And a man had seen some camels. And so there was half of the train on one side and half of the train on the other, and it had two boilers, and two funnels. And you had to have the same on both sides or it fell off. And a lady wanted to send her piano, and it was too heavy, and so they put a cow on the other side. And they got there. And then the cow had to come home again, and so they put two calves on the other side. And then the calves had to come home, and they put one on each side. And if you wanted to go across the road there was a drawbridge. And if there was a fat man the guard moved him. And it went on for thirty six years. And they have made another one."
SUBJECT = "Listowel and Ballybunion Railway, Lartigue monorail in Kerry 1888, twin boiler locomotive, balancing a piano with a cow"
ORIGIN = {
    "maker": "a guard, he is looking for a fat man",
    "today": "right down the middle, please, everybody, keep it even",
    "needs": "another calf, and somebody to stand over there",
}
ENGINE, COW, RAIL = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # it has only got one rail, and there is half a train on that side and half on that side, and the core is the steam
    PE = "it had got two boilers and two funnels and only one rail"; FY = -800
    for e in (-1, 1):
        o = P(e * 610, -110, 0)
        for i in range(13):
            z = -560 + 86 * i; [fill(w, o + P(math.cos(b) * 186, math.sin(b) * 186, z), P(math.cos(b), math.sin(b), 0), Z, (math.tau * 186 / 14 * 0.9, 12, 81), W.BLUE if (n + 3 * i) % 15 == 0 else COW if i in (2, 7, 11) else ENGINE, PE, 446, 1130) for n in range(14) for b in [math.tau * (n + 0.5 * (i % 2)) / 14] if 490 < np.linalg.norm(o + P(math.cos(b) * 186, math.sin(b) * 186, z)) < 1085]
        disc(o + P(0, 0, -606), -Z, 178, ENGINE, PE, 46, 14, lambda t: COW if t < 0.25 else W.BLUE if t > 0.8 else ENGINE)
        tube(w, [o + P(0, 180, -440), o + P(0, 380, -440), o + P(0, 560, -440), o + P(0, 640, -440)], [58, 52, 60, 96], ENGINE, PE, 9, 58, lambda t, k: COW if t > 0.85 else W.BLUE if k % 4 == 2 else ENGINE, th=13)
        for g in range(5): q = o + P(-e * 40 * g, 720 + 46 * g, -380 + 90 * g); ball(q, P(50 + 9 * g, 46 + 7 * g, 50 + 9 * g), W.BLUE if g % 2 else RAIL, PE, 26, 12) if np.linalg.norm(q) < 1030 else None
        ball(o + P(0, 200, -140), P(74, 80, 74), COW, PE, 34, 13)
    for i in range(12): z = -500 + 90 * i; [fill(w, P(x, 470 - 0.00035 * x * x, z), W.unit(P(0.0007 * x, 1, 0)), Z, (92, 13, 84), W.BLUE if (i + j_) % 8 == 0 else COW if j_ % 2 else ENGINE, "that is the cab and the driver had to lean over", 446, 1130) for j_ in range(9) for x in [(j_ - 4) * 98] if z > 100 and 500 < np.linalg.norm(P(x, 470, z)) < 1085]
    # there is the piano, it was for a lady, and there is the cow, she is only there to make it even
    PP = "there was a piano on that side and it was very heavy"; o = P(560, -450, -650); [fill(w, o + P((i - 1) * 92, (m - 0.5) * 92, 66), -Z, UP, (88, 16, 88), W.BLUE if m and i == 1 else RAIL, PP, 446, 1130) for i in range(3) for m in range(2)]; [fill(w, o + P((i - 5) * 25, -14, -20), UP, Z, (20, 14, 90), W.BLUE if i % 3 else ENGINE, PP, 446, 1130) for i in range(11)]; [fill(w, o + P(e * 142, m * 74 - 60, 0), X * e, UP, (110, 15, 70), RAIL, PP, 446, 1130) for e in (-1, 1) for m in range(3)]; fill(w, o + P(0, 104, 30), UP, X, (110, 15, 290), RAIL, PP, 446, 1130)
    PC = "and so they put a cow on the other side"; beast(w, P(-560, -560, -640), UP, W.unit(P(0.55, 0, -0.83)), COW, 1.55, legs=80, neck=(58, 46), ears=26, nose=48, tail=((-24, 20), (-20, -70)), horns=RAIL, part=PC)
    for e in (-1, 1): [fill(w, P(e * 560 + (i - 2) * 86, -580, z), UP, X, (84, 15, 82), W.BLUE if (i + (z > -650)) % 4 == 0 else ENGINE, "it was like bags on a donkey and you had to be even", 446, 1130) for i in range(5) for z in (-690, -606) if np.linalg.norm(P(e * 560 + (i - 2) * 86, -580, z)) < 1085]; [fill(w, P(e * (330 - 60 * i), -590 + 22 * i, -640), W.unit(P(0, 1, 0)), W.unit(P(-e, 0.35, 0)), (30, 24, 62), RAIL, "it was like bags on a donkey and you had to be even", 446, 1130) for i in range(5)]
    # that is the rail, there is only one, and it is up on legs like a row of capital As
    PR = "that is the rail and there was only the one"
    for i in range(23):
        z = -990 + 88 * i; q = P(0, -480, z)
        if 500 < np.linalg.norm(q) < 1085: fill(w, q, UP, Z, (44, 34, 83), W.BLUE if i % 4 == 0 else RAIL, PR, 446, 1130)
        if i % 2 == 0: [fill(w, P(e * (30 + 52 * g), -536 - 74 * g, z), W.unit(P(0, 0, -1)), W.unit(P(e * 0.7, -1, 0)), (28, 26, 82), RAIL if g % 2 else COW, PR, 446, 1130) for e in (-1, 1) for g in range(4) if np.linalg.norm(P(e * (30 + 52 * g), -536 - 74 * g, z)) < 1085]; fill(w, P(0, -680, z), -Z, X, (24, 22, 170), RAIL, PR, 446, 1130) if abs(z) < 800 else None
    PG = "and the guard said you sir, would you mind sitting over there"; c = P(130, FY + 14, -770); f = W.unit(P(0.8, 0, -0.5)); man(w, c, UP, f, ENGINE, 1.5, ((0.9, 1.7), (0.2, 0.2)), 0.1, part=PG); hd(c + UP * 294, 44, f, W.BLUE, COW, PG, False); disc(c + UP * 342, UP, 50, ENGINE, PG, 22, 13)
    for (x, z, k_, C) in ((-330, -600, 1.0, COW), (330, 640, 1.9, ENGINE), (-420, 620, 1.4, COW), (640, 420, 1.4, RAIL)): c = P(x, FY + 14, z); f = W.unit(P(-0.4 * x, 0, -500)); man(w, c, UP, f, C, 1.5, ((0.6, 0.4), (0.4, 0.3)), 0.3, part=PG); hd(c + UP * 294, 44, f, W.BLUE, RAIL if C is not RAIL else ENGINE, PG, x < 0)
    for i in range(24):
        for j_ in range(24):
            x, z = (i - 11.5) * 88, (j_ - 11.5) * 88; q = P(x, FY - 8 + 14 * math.sin(i * 0.9 + 1) * math.sin(j_ * 0.8), z)
            if np.linalg.norm(q) < 1102: fill(w, q, UP, Z, (83, 12, 83), W.BLUE if (3 * i + 5 * j_) % 17 == 0 else RAIL if i in (11, 12) else COW if (i + j_) % 2 else ENGINE if (i * j_) % 3 == 0 else RAIL, "it was in Ireland and it was all wet grass", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a piano on that side and it was very heavy", "and so they put a cow on the other side", "and the guard said you sir, would you mind sitting over there", "that is the rail and there was only the one")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "train": eye([0, 100, -1950], [0, 0, 0], 84),
    "cow": eye([-500, -100, -1850], [-440, -480, -600], 44),
    "piano": eye([650, -50, -1850], [440, -440, -600], 44),
}
PARTS = {"nucleus": "Cauldron", "membrane": "Knotwork", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fritillary", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Grasshopper", "Time", 3), ("Badger", "Charge", 4), ("Colinus", "Mass", 4), ("Elephant", "Mass", 1), ("Gallus", "Space", 4))]
HIVES = []
