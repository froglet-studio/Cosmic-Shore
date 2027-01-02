"""It is a clock and it is waiting for him to go past.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "helookedouttogetthepostandthatwastheonlytime"
SEED = 3619
NAME = "They Used to Put the Clocks Right When He Went By"
DESCRIPTION = "He got up at five. And he had a man to wake him, and the man had been a soldier, and he had to say, it is time, and he was not allowed to give in. And he had two cups of tea, and it was very weak, and he had one pipe. And he thought until seven. And then he did a lesson, and then he thought. And he had his dinner with people, and it had to be more than three and not more than nine. And then at half past three he went out. And he had a grey coat on, and he had got a stick, and it was always the same street, and there were some trees. And he went up it and down it, and it was eight times. And he breathed through his nose, and so he did not talk to you. And all the ladies along there had their clocks in their hands. And his man came along behind with a big umbrella in case. And there was only one day that he did not come. And everybody came out, and they said, is he ill. And he had got a book, and it was a new one, and he could not put it down. And he never went anywhere else at all. He never saw a hill. And he used to do a talk about London Bridge, and people thought that he was from there."
SUBJECT = "Immanuel Kant's daily walk at Konigsberg, so punctual that neighbours set their clocks by it, his servant Lampe with the umbrella, and the day he missed it reading Rousseau's Emile."
ORIGIN = {
    "maker": "somebody who always turned left",
    "today": "it is very nearly half past",
    "needs": "him to come round the corner",
}
CLOCK, LADY, STREET = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for r in range(5):                                                        # and all the clocks were waiting for him: the core is where the hands are fixed on
        R = 500 + 88 * r; k = round(math.tau * R / 104)
        for j in range(k): a = math.tau * (j + 0.5 * (r % 2)) / k; p = P(math.cos(a) * R, 150 + math.sin(a) * R, 40 - (120 if r == 4 else 0)); (fill(w, p, P(0.3 * math.cos(a) * (r == 4), 0.3 * math.sin(a) * (r == 4), -1), P(-math.sin(a), math.cos(a), 0), (82, 38 if r == 4 else 13, math.tau * R / k * 0.93), CLOCK if r in (0, 4) else W.BLUE if (j + r) % 3 else CLOCK, "they used to put the clocks right", 446, 1130) if np.linalg.norm(p) < 1106 else None)
    for h in range(12):                                                       # one to twelve
        a = math.pi / 2 - math.tau * h / 12; o = P(math.cos(a), math.sin(a), 0); [fill(w, P(0, 150, -66) + o * (690 + 0 * v) + P(-o[1], o[0], 0) * 40 * (v - (h % 3 == 0) * 0.5), P(0, 0, -1), o, (28, 30, 150), LADY, "they used to put the clocks right", 446, 1130) for v in ((0, 1) if h % 3 == 0 else (0,)) if np.linalg.norm(P(0, 150, -66) + o * 760) < 1104]
    for ang, L0, L1, wd in ((math.radians(-90 - 3), 480, 800, 46), (math.radians(90 - 105), 480, 640, 64)): o = P(math.cos(ang), math.sin(ang), 0); c0 = P(0, 0, -480); [fill(w, P(o[0] * (110 + 74 * m), 60 + o[1] * (110 + 74 * m), -500 + 26 * m * 1.2), P(0, 0, -1), o, (wd, 24, 68), W.BLUE if m % 4 == 3 else STREET, "at half past three he went out", 446, 1130) for m in range(int(L1 / 74)) if 488 < np.linalg.norm(P(o[0] * (110 + 74 * m), 60 + o[1] * (110 + 74 * m), -500 + 26 * m * 1.2))]
    for i in range(-8, 9):                                                    # it was always the same street, and there were some trees
        for j in range(-2, 3): x = 118 * i; p = P(x, -760 + 0.00004 * x * x, -330 + 112 * j - 40); (fill(w, p, UP, X, (106, 17, 112), W.BLUE if (i + j * 2) % 4 == 0 else STREET, "it was always the same street", 446, 1130) if np.linalg.norm(p) < 1104 else None)
    for n, x in enumerate((-830, -620, 620, 830)): c = P(x, -740, -90); tube(w, [c, c + UP * 190], [28, 24], STREET, "there were some trees", 7, 50) if np.linalg.norm(c) < 1104 else None; [fill(w, c + UP * 300 + np.array(W.fibonacci(26)[v], float) * P(108, 130, 100), np.array(W.fibonacci(26)[v], float), W.tangent_pair(np.array(W.fibonacci(26)[v], float))[0], (62, 13, 62), W.BLUE if v % 4 == 0 else STREET, "there were some trees", 446, 1130) for v in range(26) if np.linalg.norm(c + UP * 300 + np.array(W.fibonacci(26)[v], float) * P(108, 130, 100)) < 1104]
    k_ = P(-130, -740, -640); f = W.unit(P(1, 0, -0.35)); man(w, k_, UP, f, CLOCK, 2.1, ((1.3, 1.1), (0.8, 0.9)), 0.55, part="he had a grey coat on and he had got a stick"); hk = k_ + UP * 404; hd(hk, 68, f, W.BLUE, CLOCK, "he had a grey coat on and he had got a stick"); [fill(w, hk + P(math.cos(q) * 78, 62, math.sin(q) * 78), UP + P(math.cos(q), 0, math.sin(q)) * 0.4, P(-math.sin(q), 0, math.cos(q)), (52, 14, 78), CLOCK if z_ % 2 else W.BLUE, "he had a grey coat on and he had got a stick", 446, 1130) for z_ in range(6) for q in [math.tau * z_ / 6]]; rod(k_ + P(190, 230, -60), k_ + P(230, 0, -70), 20, W.BLUE, "he had a grey coat on and he had got a stick", 46)
    lm = P(-480, -735, -600); man(w, lm, UP, f, LADY, 1.8, ((1.2, 2.5), (0.9, 0.9)), 0.5, part="his man came along behind with a big umbrella in case"); hd(lm + UP * 346, 58, f, W.BLUE, STREET, "his man came along behind with a big umbrella in case"); ub = lm + P(90, 560, -20); [fill(w, ub + P(math.cos(q), 0, math.sin(q)) * (56 + 62 * v) - UP * 14 * v * v, UP + P(math.cos(q), 0, math.sin(q)) * 0.32 * v, P(math.cos(q), 0, math.sin(q)), (math.tau * (56 + 62 * v) / 8 * 0.9, 14, 58), W.BLUE if z_ % 2 else LADY, "his man came along behind with a big umbrella in case", 446, 1130) for v in range(3) for z_ in range(8) for q in [math.tau * z_ / 8]]
    for n in range(6):                                                        # and all the ladies along there had their clocks in their hands
        c = P((-1, 1)[n % 2] * (330 + 230 * (n // 2)) + 60, -730, -330 + 60 * (n // 2)) if n % 2 else P(-330 - 230 * (n // 2), -730, -250); f_ = W.unit(P(-c[0] * 0.6, 0.1, -700)); (man(w, c, UP, f_, LADY, 1.55, ((1.5, 1.9), (1.5, 1.9)), 0.05, part="all the ladies had their clocks in their hands"), hd(c + UP * 300, 54, f_, W.BLUE, CLOCK, "all the ladies had their clocks in their hands", 1.3), disc(c + UP * 290 + f_ * 150, f_, 62, CLOCK, "all the ladies had their clocks in their hands", 28, 15, lambda t: CLOCK if t > 0.6 else W.BLUE)) if 640 < np.linalg.norm(c) < 1060 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had a grey coat on and he had got a stick", "his man came along behind with a big umbrella in case", "all the ladies had their clocks in their hands", "at half past three he went out", "there were some trees")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "clock": eye([0, 80, -2050], [0, 0, 0], 82),
    "him": eye([420, -480, -1700], [-60, -280, -80], 68),
    "ladies": eye([820, -300, -1500], [260, -260, -60], 72),
}
PARTS = {"nucleus": "Clocks", "membrane": "Pendulums", "cytoplasm": ("Sandglass", "even"), "sky": "Streetlamps"}
FLORA = [
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maize", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Helix", "Mass", 4), ("Rootvole", "Time", 3), ("Lacewing", "Charge", 5), ("Manis", "Space", 4), ("Squirrel", "Mass", 3))]
HIVES = []
