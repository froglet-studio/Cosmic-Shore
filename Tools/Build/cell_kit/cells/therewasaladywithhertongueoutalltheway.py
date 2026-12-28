"""There is a lady and she is throwing her hat up, and there is a bridge.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therewasaladywithhertongueoutalltheway"
SEED = 3757
NAME = "They All Wanted to Be the First One to Do Something"
DESCRIPTION = "There was a gap, and there was water in it, and it was very cold, and there was a wind that would take your teeth out. And everybody said, you will never do it. And he did it, and it was red. And the day before they let the cars go on it they let the people. And they had been there since six in the morning, and there was a hooter. And they ran. And everybody wanted to be the first one to do something. And there was a boy who was the first to run over it, and there were two sisters, and they were the first on roller skates. And there was a man who went over on stilts. And there was one who did it backwards, and there was a lady with her tongue out all the way, and she was the first at that. And there was somebody with a tuba. And there was a man who walked on the line down the middle with his eyes shut, and he was counting. And there was a cat. And two hundred thousand of them did it, and they went over, and then they turned round, and there it all was from the other side. And they had fifty thousand hot dogs. And it was foggy, and the top of it had gone. And at six o'clock they made everybody get off. And it was quiet. And it hummed a bit. And there was a hat on it."
SUBJECT = "Pedestrian Day on the Golden Gate Bridge, 27 May 1937, when people competed to be the first to cross on stilts, skates or backwards."
ORIGIN = {
    "maker": "a man they said would never do it",
    "today": "the day before the cars",
    "needs": "a hat, somebody has left theirs",
}
BRIDGE, PEOPLE, BAY = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # there was a gap, and he did it, and it was red
    DK = -620; TX = 640
    for n in range(33):
        x = -1020 + 63.75 * n
        for j_ in range(-3, 4):
            q = P(x, DK + 26 * (1 - (x / 1020) ** 2), 62 * j_ - 60)
            if np.linalg.norm(q) < 1105: fill(w, q, UP, X, (57, 10, 60), W.BLUE if j_ == 0 and n % 2 else BRIDGE if (n + j_) % 5 else PEOPLE, "the day before the cars they let the people", 446, 1130)
        for z in (-276, 156):
            q = P(x, DK - 26 + 26 * (1 - (x / 1020) ** 2), z)
            if np.linalg.norm(q) < 1105: fill(w, q - UP * 20, Z, W.unit(P(1, 0.9 if n % 2 else -0.9, 0)), (15, 14, 82), BRIDGE, "he did it and it was red", 446, 1130)
    for e in (-1, 1):
        for z in (-276, 156):
            for m in range(17):
                y = -760 + 80 * m; wd = 74 - 2.4 * m; q = P(TX * e, y, z)
                if np.linalg.norm(q) < 1110: fill(w, q, -Z, UP, (wd, 34, 75), W.BLUE if m in (6, 11) else BRIDGE, "he did it and it was red", 446, 1130); fill(w, q + P(0, 0, -26 if z < 0 else 26), -Z, UP, (wd * 0.45, 13, 75), BRIDGE if m % 2 else BAY, "he did it and it was red", 446, 1130)
        for m, y in enumerate((-250, 10, 250, 450)):
            [fill(w, P(TX * e, y + 28 * r, -246 + 47 * (i + 0.5)), X, Z, (26, 46 - 6 * m, 43), W.BLUE if r == 1 else BRIDGE, "he did it and it was red", 446, 1130) for i in range(8) for r in range(2)]
    # the big wires came down and they went up again
    for z in (-276, 156):
        last = None
        for n in range(45):
            x = -1010 + 2020 * n / 44; y = -480 + 1008 * (x / TX) ** 2 if abs(x) <= TX else 528 - 820 * (abs(x) - TX) / 370; q = P(x, y, z)
            if np.linalg.norm(q) > 1100: last = None; continue
            if last is not None: fill(w, (q + last) / 2, Z, W.unit(q - last), (27, 27, np.linalg.norm(q - last) * 0.92), W.BLUE if n % 7 == 0 else BRIDGE, "the big wires came down and went up again", 446, 1130)
            last = q
            if n % 2 == 0 and y > DK + 90 and abs(abs(x) - TX) > 40: rod(q - UP * 20, P(x, DK + 40, z), 7, W.BLUE if n % 4 else BAY, "the big wires came down and went up again", 62)
    # everybody wanted to be the first one to do something
    def one(x, z, k_, C_, h_, arms, up=0, hair=None): b = P(x, DK + 32 + 24 * (1 - (x / 1020) ** 2) + up, z); g = P(math.cos(h_), 0, math.sin(h_)); man(w, b, UP, g, C_, k_, arms, 0.6, part="everybody wanted to be the first one"); h = b + UP * 196 * k_; hd(h, 33 * k_, g, W.BLUE, hair or C_, "everybody wanted to be the first one"); return b, g, h
    b, g, h = one(-330, -215, 1.15, PEOPLE, 0.2, ((1.0, 1.9), (1.0, 1.9)), up=230)
    for e in (-1, 1): rod(b + P(20, 20, 40 * e), P(-330 + 60 * e, DK + 40, -215 + 30 * e), 13, BAY, "there was a man who went over on stilts", 46)
    b, g, h = one(-60, -235, 1.05, BAY, -0.3, ((0.8, 2.4), (0.8, 0.9)), up=30, hair=PEOPLE); [ball(b + P(22 * i, -14, 20 * j_), 13, W.BLUE, "two sisters on roller skates", 12, 7) for i in (-1, 1) for j_ in (-1, 1)]
    b, g, h = one(110, -230, 1.05, PEOPLE, 2.9, ((0.9, 2.4), (0.8, 0.9)), up=30); [ball(b + P(22 * i, -14, 20 * j_), 13, W.BLUE, "two sisters on roller skates", 12, 7) for i in (-1, 1) for j_ in (-1, 1)]
    b, g, h = one(400, -215, 1.45, BAY, 3.3, ((1.3, 1.6), (1.3, 1.5))); T = b + g * 40 + UP * 150; tube(w, [T - UP * 60, T + UP * 20, T + UP * 120 + g * 20, T + UP * 210 + g * 70], [26, 38, 54, 104], PEOPLE, "there was somebody with a tuba", 11, 38, lambda t, k: W.BLUE if t > 0.92 else PEOPLE)
    for n in range(34): x = -960 + 1920 * ((n * 0.618) % 1); z = -190 + 300 * ((n * 0.7549) % 1); (one(x, z, 0.8 + 0.2 * (n % 3), (PEOPLE, BAY, PEOPLE)[n % 3], n * 2.4, ((0.5, 2.5 if n % 2 else 0.6), (0.5, 2.5 if n % 4 == 1 else 0.7))) if z > -150 and np.linalg.norm(P(x, DK + 250, z)) > 500 and np.linalg.norm(P(x, DK, z)) < 1040 else None)
    # there was a hat on it, and it hummed a bit
    H_ = P(-640, 640, -60); disc(H_, W.unit(P(0.2, 1, -0.3)), 92, PEOPLE, "there was a hat on it", 32, 11); ball(H_ + UP * 26, P(50, 44, 50), PEOPLE, "there was a hat on it", 22, 10, lambda q: W.BLUE if q[1] < 0.1 else PEOPLE)
    # it was foggy, and the top of it had gone, and underneath it was very cold
    for r in range(6):
        R = 330 + 130 * r; k = round(math.tau * R / 124); [fill(w, P(math.cos(a) * R, -850 + 30 * math.sin(4 * a + r), math.sin(a) * R), W.unit(UP + 0.35 * P(math.cos(4 * a), 0, math.sin(3 * a + r))), P(-math.sin(a), 0, math.cos(a)), (118, 11, 116), W.BLUE if (n * 3 + r) % 5 == 0 else BAY, "water in it and it was very cold", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 880) < 1130]
    for n, (x, y, z) in enumerate(((620, 640, 40), (820, 520, -120), (440, 720, 160), (-760, 470, 160), (-120, 720, 420), (160, 640, 560))): [fill(w, P(x, y, z) + q * P(130, 46, 90), W.unit(q * P(0.5, 1, 0.6)), X, (32, 10, 74), W.BLUE, "it was foggy and the top of it had gone", 446, 1130) for i, q in enumerate(W.fibonacci(46)) if i % 3 and np.linalg.norm(P(x, y, z) + q * P(130, 46, 90)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was somebody with a tuba", "there was a man who went over on stilts", "two sisters on roller skates", "there was a hat on it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "people": eye([-150, -350, -1500], [0, -480, -220], 60),
    "tuba": eye([150, -300, -1300], [420, -440, -200], 46),
    "along": eye([-1500, -100, -700], [0, -250, -60], 64),
}
PARTS = {"nucleus": "Gramophones", "membrane": "Rainclouds", "cytoplasm": ("Spore", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "DevilsClaw", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Nyctosaurus", "Time", 4), ("Smilodon", "Charge", 2), ("Megaloceros", "Mass", 2), ("Saiga", "Space", 4), ("MuskOx", "Mass", 2))]
HIVES = []
